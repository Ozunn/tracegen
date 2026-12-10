"""Unificazione feature grammaticali (D02-B)."""
from __future__ import annotations

from typing import Any


UNK = "UNKNOWN"
NA = "N/A"


def is_var(v: Any) -> bool:
    return isinstance(v, str) and v.startswith("?")


def unify(a: dict, b: dict) -> dict | None:
    """Unifica due feature-structure flat. None = incompatibile."""
    out = dict(a)
    for k, vb in b.items():
        if k not in out:
            out[k] = vb
            continue
        va = out[k]
        if va == vb:
            continue
        if va in (None, UNK, NA) and vb not in (None, UNK):
            out[k] = vb
            continue
        if vb in (None, UNK, NA) and va not in (None, UNK):
            continue
        if is_var(va):
            out[k] = vb
            continue
        if is_var(vb):
            continue
        if va != vb:
            return None
    return out


def compatible(a: dict, b: dict, keys: list[str]) -> bool:
    u = unify({k: a.get(k) for k in keys}, {k: b.get(k) for k in keys})
    return u is not None
