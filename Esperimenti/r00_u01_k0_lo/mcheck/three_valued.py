"""Logica a tre valori per E/A/W (LO-02)."""
from __future__ import annotations

TRUE, FALSE, UNKNOWN = "TRUE", "FALSE", "UNKNOWN"


def or3(vals: list[str]) -> str:
    if any(v == TRUE for v in vals):
        return TRUE
    if vals and all(v == FALSE for v in vals):
        return FALSE
    return UNKNOWN


def and3(vals: list[str]) -> str:
    if any(v == FALSE for v in vals):
        return FALSE
    if vals and all(v == TRUE for v in vals):
        return TRUE
    return UNKNOWN


def max_w(vals: list[float | None]) -> float | None:
    """None = infinito / non definito."""
    if any(v is None for v in vals):
        return None
    return max(vals) if vals else None
