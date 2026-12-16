"""Lettura dei contratti. Il file principale resta corto; le porte nuove stanno accanto."""
from __future__ import annotations

import json
from pathlib import Path


def read_contracts(path: str) -> dict:
    base = Path(__file__).with_name("semantic_contracts.json")
    target = Path(path) if path else base
    data = json.loads(target.read_text(encoding="utf-8"))
    if path:
        return data
    folder = Path(__file__).with_name("contracts")
    if not folder.is_dir():
        return data
    for item in sorted(folder.glob("*.json")):
        extra = json.loads(item.read_text(encoding="utf-8"))
        data.setdefault("contracts", []).extend(extra.get("contracts") or [])
    return data
