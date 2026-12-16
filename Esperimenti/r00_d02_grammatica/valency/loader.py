"""Caricamento frame di valenza multipli."""
from __future__ import annotations

import json
from pathlib import Path

PATH = Path(__file__).resolve().parent / "frames.jsonl"
_CACHE = None


def load_frames() -> dict[str, list[dict]]:
    global _CACHE
    if _CACHE is not None:
        return _CACHE
    by = {}
    for line in PATH.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        by.setdefault(row["lemma"].casefold(), []).append(row)
    _CACHE = by
    return by


def categories_for_lemma(lemma: str) -> set[str]:
    return {f["syntactic_category"] for f in load_frames().get(lemma.casefold(), [])}
