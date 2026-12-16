"""Azioni laboratorio S02 — famiglie e libro misto (CURRENT intatto)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.adapters.paths import LAB, ensure_lab_on_path
from app.services.symbolic_experiment import current_book_hash

OUT = LAB / "symbolic" / "out"


def list_family_ids() -> list[str]:
    ensure_lab_on_path()
    from symbolic.family_contract import ensure_builtin_families, list_families

    ensure_builtin_families()
    return list_families()


def load_family_payload(family_id: str) -> dict[str, Any]:
    ensure_lab_on_path()
    from symbolic.family_contract import load_family

    h0 = current_book_hash()
    loaded = load_family(family_id)
    loaded["current_unchanged"] = current_book_hash() == h0
    return loaded


def build_mixed_book_payload() -> dict[str, Any]:
    ensure_lab_on_path()
    from symbolic.coexistence import build_mixed_book

    h0 = current_book_hash()
    book = build_mixed_book()
    book["current_hash_before"] = h0
    book["current_hash_after"] = current_book_hash()
    book["current_unchanged"] = book["current_hash_before"] == book["current_hash_after"]
    return book


def page_preview_text(page: dict[str, Any]) -> str:
    path = page.get("path") or []
    return (
        f"ID {page.get('page_id')}\n"
        f"Famiglia {page.get('family_id')} · percorso {page.get('path_label')}\n"
        f"Simbolo principale: {page.get('symbol')}\n"
        f"Miniatura: {page.get('miniature')}\n"
        f"Parola: {page.get('form')}\n"
        f"Sequenza ammessa: {' → '.join(path)}\n"
        f"Schema: {page.get('schema_name')}"
    )


def save_family_lex_overlay(family_id: str, lexica: dict[str, list[str]]) -> Path:
    """Overlay sperimentale — non sovrascrive il JSON famiglia builtin."""
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"S02_LEX_OVERLAY_{family_id}.json"
    path.write_text(
        json.dumps(
            {"family_id": family_id, "lexica": lexica, "experimental": True},
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    return path
